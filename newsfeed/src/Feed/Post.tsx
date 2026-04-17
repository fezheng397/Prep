import { forwardRef } from 'react';
import type { Post as PostType } from '../api/posts/types';

interface PostProps {
  post: PostType;
}

export const Post = forwardRef<HTMLLIElement, PostProps>(({ post }, ref) => {
  return (
    <li className="post" ref={ref}>
      <span>
        {post.author.first_name} {post.author.last_name} -{' '}
      </span>
      <p>{post.content}</p>
    </li>
  );
});
