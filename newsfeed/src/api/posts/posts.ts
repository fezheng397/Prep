import { BASE_URL } from '../client';
import type { PostsResponse } from './types';

interface GetPostsParams {
  cursor?: string;
  limit?: number;
}

export async function getPosts({ cursor, limit }: GetPostsParams) {
  try {
    const response = await fetch(
      `${BASE_URL}/posts?limit=${limit}${cursor ? `&cursor=${cursor}` : ''}`,
    );

    const postsResponse = (await response.json()) as PostsResponse;

    if (!response.ok) {
      throw new Error(response.detail);
    }

    return postsResponse;
  } catch (e) {
    console.log('Error: ', String(e));
    if (e instanceof Error) {
      throw e;
    }
    throw new Error(String(e));
  }
}
